import numpy as np

def coeffs(nf):
    b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2)
    return b0, b1

# Check 1: nf=16, near the top of the conformal window -> small (perturbatively reliable) alpha_*.
res = qcd_banks_zaks_fixed_point(16)
b0, b1 = coeffs(16)
assert abs(res['alpha_star'] - (-b0 / b1)) < 1e-8, f"alpha_star wrong: {res['alpha_star']} vs {-b0/b1}"
# omega = d beta/d alpha at * = -b0^2/b1 (closed form)
assert abs(res['omega_slope'] - (-b0**2 / b1)) < 1e-6, f"omega wrong: {res['omega_slope']} vs {-b0**2/b1}"
# IR RG flow (solve_ivp) must converge onto the fixed point.
assert abs(res['alpha_ir_flow'] - res['alpha_star']) < 1e-4, \
    f"IR flow did not reach FP: {res['alpha_ir_flow']} vs {res['alpha_star']}"
# IR-attractive: positive slope.
assert res['omega_slope'] > 0.0

# Check 2: nf=12 -> alpha_* = -b0/b1 = 0.75398...
res12 = qcd_banks_zaks_fixed_point(12)
b0b, b1b = coeffs(12)
assert abs(res12['alpha_star'] - (-b0b / b1b)) < 1e-8, f"nf=12 alpha_star wrong: {res12['alpha_star']}"
assert abs(res12['alpha_star'] - 0.7539810) < 1e-5

# Check 3: outside the conformal window (nf=6, real QCD) there is no perturbative IRFP -> raises.
raised = False
try:
    qcd_banks_zaks_fixed_point(6)
except ValueError:
    raised = True
assert raised, "nf=6 should not have a perturbative Banks-Zaks fixed point"

print("qcd_banks_zaks_fixed_point OK:", res['alpha_star'], res['omega_slope'], res12['alpha_star'])
