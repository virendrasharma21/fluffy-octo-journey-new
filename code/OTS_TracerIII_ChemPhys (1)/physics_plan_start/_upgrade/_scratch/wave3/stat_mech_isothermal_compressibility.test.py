# Test for stat_mech_isothermal_compressibility (general EOS, real derivative).
# Ideal gas V = n R T / P -> kappa_T = 1/P (closed form).
n_mol = 1.0
ideal_V = lambda P, T: n_mol * R_gas * T / P
P0, T0 = 1.0e5, 300.0
kT = stat_mech_isothermal_compressibility(ideal_V, P0, T0)

# proposed_check value: kappa_T = 1/P = 1e-5 /Pa at P=1e5
assert abs(kT - 1.0 / P0) < 1e-12, ("ideal-gas kappa_T", kT, 1.0 / P0)
assert abs(kT - 1.0e-5) < 1e-15, ("expected 1e-5", kT)

# Limiting / closed-form cross-check on a NON-ideal EOS where the symbolic
# path is exercised: van der Waals V solved implicitly is awkward, so use an
# explicit polytropic-style EOS V(P,T) = A*T / P**alpha with a known derivative:
#   dV/dP = -alpha*A*T*P**(-alpha-1);  kappa_T = -(dV/dP)/V = alpha/P.
A, alpha = 2.5, 0.8
poly_V = lambda P, T: A * T / P**alpha
kT2 = stat_mech_isothermal_compressibility(poly_V, P0, T0)
assert abs(kT2 - alpha / P0) < 1e-9 * (alpha / P0), ("polytropic kappa_T", kT2, alpha / P0)

# Numeric-only callable (no sympy expr) must still work via finite difference.
import numpy as _np
fd_V = lambda P, T: float(_np.exp(-P / 5.0e5) * T)   # V = T*exp(-P/5e5)
kT3 = stat_mech_isothermal_compressibility(fd_V, P0, T0)
# dV/dP = -(1/5e5) V  => kappa_T = 1/5e5
assert abs(kT3 - 1.0 / 5.0e5) < 1e-6 * (1.0 / 5.0e5), ("fd kappa_T", kT3, 1.0 / 5.0e5)

# Consistency with the fluctuation-form helper that this y_as_x references:
# isothermal_compressibility_from_fluctuations(V, T, <(dN)^2>, N) = <(dN)^2> V/(N^2 kB T).
# For an ideal gas in the grand canonical ensemble <(dN)^2> = N, giving kappa_T = V/(N kB T)
# = 1/P. Check the helper reproduces 1/P with V = N kB T / P.
N_part = 1.0e23
V_ig = N_part * k_B * T0 / P0
kT_fluc = isothermal_compressibility_from_fluctuations(V_ig, T0, N_part, N_part)
assert abs(kT_fluc - 1.0 / P0) < 1e-9 * (1.0 / P0), ("fluctuation kappa_T", kT_fluc, 1.0 / P0)
print("stat_mech_isothermal_compressibility OK", kT, kT2, kT3, kT_fluc)
