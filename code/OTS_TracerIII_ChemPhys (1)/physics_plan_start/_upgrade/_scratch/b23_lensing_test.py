Gpc = 3.0857e25  # metres per Gpc
chi_s = 3.0 * Gpc
A = 1.0e-30  # arbitrary positive amplitude

def P_delta(k, chi):
    return A * k**-2.0

Cl = m.gr_weak_lensing_convergence_power(1000.0, P_delta, chi_s)
assert Cl > 0, Cl
assert np.isfinite(Cl), Cl

# Analytic cross-check for P_delta = A k^-2 = A (chi/l)^2:
#   integrand = W^2/chi^2 * A (chi/l)^2 = A/l^2 * W^2,  W = pref*chi*(chi_s-chi)/chi_s
#   integral_0^{chi_s} W^2 dchi = pref^2 * chi_s^3 / 30   (Beta integral)
H0 = 2.18e-18
Om = 0.315
cc = const.c
pref = 1.5 * (H0 / cc)**2 * Om
analytic = (A / 1000.0**2) * pref**2 * chi_s**3 / 30.0
assert abs(Cl - analytic) < 1e-3 * analytic, (Cl, analytic)

# Linearity of the Limber integral: doubling the amplitude doubles C_l.
def P_2A(k, chi):
    return 2.0 * A * k**-2.0
Cl_2A = m.gr_weak_lensing_convergence_power(1000.0, P_2A, chi_s)
assert abs(Cl_2A - 2.0 * Cl) < 1e-6 * 2.0 * Cl, (Cl_2A, Cl)

# Second independent closed-form cross-check with P_delta = A k^-1 = A (chi/l):
#   integrand = (W^2/chi^2) A chi/l = (A/l) W^2/chi,  integral_0^{chi_s} W^2/chi dchi
#   = pref^2/chi_s^2 * integral chi (chi_s-chi)^2 dchi = pref^2/chi_s^2 * chi_s^4/12.
def P_km1(k, chi):
    return A * k**-1.0
Cl_km1 = m.gr_weak_lensing_convergence_power(1000.0, P_km1, chi_s)
analytic_km1 = (A / 1000.0) * pref**2 * chi_s**2 / 12.0
assert abs(Cl_km1 - analytic_km1) < 1e-3 * analytic_km1, (Cl_km1, analytic_km1)

# l-scaling for P_delta = A k^-2: integrand carries A (chi/l)^2 -> C_l ∝ 1/l^2.
Cl_l2000 = m.gr_weak_lensing_convergence_power(2000.0, P_delta, chi_s)
assert abs(Cl_l2000 - Cl / 4.0) < 1e-3 * (Cl / 4.0), (Cl_l2000, Cl)
print("lensing ok", Cl, analytic, Cl_km1, analytic_km1)