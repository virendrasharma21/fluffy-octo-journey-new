# ---- 1. reynolds_film_drainage_rate -----------------------------------------
h0, R, mu, F, t = 1e-6, 1e-3, 1e-3, 1e-6, 10.0
h_num = m.reynolds_film_drainage_rate(h0, R, mu, F, t)
# closed form (constant R): h(t) = h0 / sqrt(1 + 4 F h0^2 t/(3 mu pi R^4))
h_cf = h0 / math.sqrt(1.0 + 4.0 * F * h0**2 * t / (3.0 * mu * math.pi * R**4))
assert abs(h_num - h_cf) / h_cf < 1e-6, (h_num, h_cf)
# t=0 -> h0
assert abs(m.reynolds_film_drainage_rate(h0, R, mu, F, 0.0) - h0) < 1e-18
# t -> inf decays ~ t^{-1/2}: ratio of h at 4t vs t approaches 1/2 for large t
hA = m.reynolds_film_drainage_rate(h0, R, mu, F, 1e7)
hB = m.reynolds_film_drainage_rate(h0, R, mu, F, 4e7)
assert abs(hB / hA - 0.5) < 0.02, (hA, hB, hB / hA)
# variable R(h): film flattening R = R0 * (h0/h)^0.25 (spreads as it thins) -> still finite, monotone
hv = m.reynolds_film_drainage_rate(h0, R, mu, F, t, R_of_h=lambda h: R * (h0 / max(h, 1e-12))**0.25)
assert 0.0 < hv < h0, hv
print("reynolds_film_drainage_rate OK", h_num, h_cf, hv)

# ---- 2. soft_matter_maier_saupe_nematic_ordering ----------------------------
# ratio U/(k_B T) ~ 4.55 -> ordered first-order root S ~ 0.43
ratio = 4.55
U = 1e-20
T_ni = U / (k_B * ratio)
S_ni = m.soft_matter_maier_saupe_nematic_ordering(T_ni, U)
assert 0.30 < S_ni < 0.55, S_ni
# deep nematic (low T, large ratio) -> S -> 1
S_lo = m.soft_matter_maier_saupe_nematic_ordering(U / (k_B * 30.0), U)
assert S_lo > 0.9, S_lo
# isotropic (high T, ratio well below ~4.54) -> only S = 0
S_hi = m.soft_matter_maier_saupe_nematic_ordering(U / (k_B * 3.0), U)
assert S_hi == 0.0, S_hi
print("maier_saupe OK", S_ni, S_lo, S_hi)

# ---- 3. soft_matter_optical_trapping_stiffness_gradient ---------------------
nb, nm, Rr, lam, P, w0 = 1.57, 1.33, 0.5e-6, 1064e-9, 0.1, 1e-6
F_rho = m.soft_matter_optical_trapping_stiffness_gradient(nb, nm, Rr, lam, P, w0, rho=w0 / 2)
# restoring (toward axis) => negative radial force; finite, not absurd magnitude
assert F_rho < 0.0, F_rho
assert 1e-16 < abs(F_rho) < 1e-9, F_rho
# rho = 0 -> 0 by symmetry
F0 = m.soft_matter_optical_trapping_stiffness_gradient(nb, nm, Rr, lam, P, w0, rho=0.0)
assert abs(F0) < 1e-25, F0
# closed-form cross-check of the gradient force at z=0: F = pref * (-4 rho I / w0^2)
mrel = nb / nm
pref = (2.0 * math.pi * nm * Rr**3 / c) * ((mrel**2 - 1.0) / (mrel**2 + 2.0))
rho_t = w0 / 2
I_loc = (2.0 * P / (math.pi * w0**2)) * math.exp(-2.0 * rho_t**2 / w0**2)
gradI_cf = -4.0 * rho_t * I_loc / w0**2
F_cf = pref * gradI_cf
assert abs(F_rho - F_cf) / abs(F_cf) < 1e-6, (F_rho, F_cf)
print("optical_gradient OK", F_rho, F_cf)

# ---- 4. creep_compliance_sls ------------------------------------------------
J0, J1, tau_ret = 1e-9, 5e-9, 2.0
tt = 3.0
# narrow log-Gaussian approx delta in tau, normalized to total weight J1 under dtau integration
s = 0.04  # width in ln tau
tau_grid = np.exp(np.linspace(math.log(tau_ret) - 8 * s, math.log(tau_ret) + 8 * s, 4001))
def L_delta(tau):
    return J1 * math.exp(-(math.log(tau / tau_ret))**2 / (2 * s**2)) / (tau * s * math.sqrt(2 * math.pi))
J_num = m.creep_compliance_sls(J0, L_delta, tt, tau_grid)
J_cf = J0 + J1 * (1.0 - math.exp(-tt / tau_ret))
assert abs(J_num - J_cf) / J_cf < 5e-3, (J_num, J_cf)
# t -> inf -> J0 + total weight (J1)
J_inf = m.creep_compliance_sls(J0, L_delta, 1e6, tau_grid)
assert abs(J_inf - (J0 + J1)) / (J0 + J1) < 5e-3, (J_inf, J0 + J1)
print("creep_compliance_sls OK", J_num, J_cf, J_inf)

# ---- 5. kramers_kronig_optical ----------------------------------------------
# Lorentzian absorption -> KK must reproduce the Lorentzian real index.
A, w0L, gam = 1.0, 5.0, 0.5
def k_of(w):
    return A * gam * w / ((w0L**2 - w**2)**2 + gam**2 * w**2)
def n1_of(w):
    return A * (w0L**2 - w**2) / ((w0L**2 - w**2)**2 + gam**2 * w**2)
# dense uniform grid; choose target on a grid node so symmetric exclusion is clean
w_max = 60.0
N = 240001
wgrid = np.linspace(1e-6, w_max, N)
kvals = k_of(wgrid)
# pick a target frequency that lands exactly on a node, away from w0 and from the ends
target_idx = int(round((8.0 - wgrid[0]) / (wgrid[1] - wgrid[0])))
w_t = float(wgrid[target_idx])
n1_num = m.kramers_kronig_optical(kvals, wgrid, w_t)
n1_exact = n1_of(w_t)
assert abs(n1_num - n1_exact) < 0.02 * max(abs(n1_exact), 1e-3), (n1_num, n1_exact)
# a second sample on the other side of the resonance
target_idx2 = int(round((3.0 - wgrid[0]) / (wgrid[1] - wgrid[0])))
w_t2 = float(wgrid[target_idx2])
n1_num2 = m.kramers_kronig_optical(kvals, wgrid, w_t2)
n1_exact2 = n1_of(w_t2)
assert abs(n1_num2 - n1_exact2) < 0.02 * max(abs(n1_exact2), 1e-3), (n1_num2, n1_exact2)
print("kramers_kronig OK", n1_num, n1_exact, n1_num2, n1_exact2)
