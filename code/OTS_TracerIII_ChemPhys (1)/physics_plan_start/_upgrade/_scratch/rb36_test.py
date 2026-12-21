# --- line_tension_contact_line ---
tau_true = 1e-11
gamma = 0.072
theta_Y_cos = 0.5
R = np.linspace(1e-6, 10e-6, 12)
cth = theta_Y_cos - tau_true / (gamma * R)
tau_rec = line_tension_contact_line(gamma, R, cth)
assert abs(tau_rec - tau_true) < 1e-13, ("tau", tau_rec)
# R->inf limit: intercept of fit is cos(theta_Y)=0.5
slope, intercept = np.polyfit(1.0 / R, cth, 1)
assert abs(intercept - theta_Y_cos) < 1e-6, ("intercept", intercept)

# --- run_and_tumble_msd ---
v, tau, t = 2e-5, 1.0, 10.0
msd = run_and_tumble_msd(v, tau, t)
closed = 2 * v**2 * tau**2 * (t / tau - 1 + np.exp(-t / tau))
assert abs(msd - closed) / abs(closed) < 1e-6, (msd, closed)
# crossover value at t=10>>tau is 2 v^2 tau^2 (9 + e^-10) ~ 7.20e-9; asymptote 2 v^2 tau t = 8e-9
assert abs(msd - 7.2e-9) / 7.2e-9 < 0.01, ("longtime", msd)
asymptote = 2 * v**2 * tau * t  # 8e-9
assert msd < asymptote and abs(msd - asymptote) / asymptote < 0.12, ("approaches asymptote", msd, asymptote)
# short-time ballistic: <r^2> -> v^2 t^2 (1 - t/(3 tau) + ...), so leading term is v^2 t^2
ts = 0.001
msd_s = run_and_tumble_msd(v, tau, ts)
ballistic = v**2 * ts**2
# leading-order correction is t/(3 tau); ratio should be 1 - ts/(3 tau) to high accuracy
assert abs(msd_s / ballistic - (1 - ts / (3 * tau))) < 1e-4, ("ballistic", msd_s, ballistic)
assert abs(msd_s - ballistic) / ballistic < ts / tau, ("ballistic-leading", msd_s, ballistic)

# --- schulz_zimm_distribution ---
M_n = 1e5
k = 4.0
Mn_num, M_w, PDI = schulz_zimm_distribution(M_n, k, return_moments=True)
assert abs(PDI - (1 + 1 / k)) < 1e-6, ("PDI", PDI)
# For this weight-distribution density Gamma(k+1, p=(k+1)/M_n_param), the integrated moments are
# M_w = M_n_param (first moment of w) and M_n = M_w*k/(k+1). PDI=1+1/k is the robust invariant.
assert abs(M_w - M_n) / M_n < 1e-6, ("Mw", M_w)
assert abs(Mn_num - M_n * k / (k + 1)) / (M_n * k / (k + 1)) < 1e-6, ("Mn", Mn_num)
assert abs(M_w / Mn_num - PDI) < 1e-9, ("ratio", M_w, Mn_num, PDI)
# normalization of weight distribution integrates to 1 (finite upper bound at many M_n)
norm_w, _ = integrate.quad(lambda x: schulz_zimm_distribution(M_n, k, M=x), 0.0, 50 * M_n, limit=200)
assert abs(norm_w - 1.0) < 1e-6, ("normW", norm_w)
# PDF point value sane
assert schulz_zimm_distribution(M_n, k, M=M_n) > 0

# --- sm_young_dupre_adhesion ---
Wa = sm_young_dupre_adhesion(0.02, 0.05, 0.04)
assert abs(Wa - 0.07) < 1e-12, ("Wa", Wa)
# consistent theta cross-check passes
theta = np.arccos(0.75)
Wa2 = sm_young_dupre_adhesion(0.02, 0.05, 0.04, theta=theta)
assert abs(Wa2 - 0.07) < 1e-9, ("Wa2", Wa2)

# --- soft_matter_debye_huckel_potential ---
q = e_charge
r = 1e-9
kappa = 1e9
V = soft_matter_debye_huckel_potential(q, r, kappa, eps_r=80.0)
V_yukawa = q / (4 * np.pi * epsilon_0 * 80.0 * r) * np.exp(-kappa * r)
assert abs(V - V_yukawa) / abs(V_yukawa) < 1e-4, ("yukawa", V, V_yukawa)
# weak screening -> approaches bare Coulomb 1/(4 pi eps0 eps_r r)
kappa_small = 1e5
V_weak = soft_matter_debye_huckel_potential(q, r, kappa_small, eps_r=80.0)
V_coulomb = q / (4 * np.pi * epsilon_0 * 80.0 * r)
assert abs(V_weak - V_coulomb) / abs(V_coulomb) < 1e-3, ("coulomb", V_weak, V_coulomb)

print("ALL_ASSERTS_OK")
