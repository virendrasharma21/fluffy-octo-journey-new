# ---- age_of_universe_approx ----
# Planck LCDM ~13.7 Gyr
H0 = 2.27e-18
t0 = m.age_of_universe_approx(H0, Omega_m=0.315, Omega_L=0.685, Omega_r=9.2e-5)
assert 4.0e17 < t0 < 4.6e17, t0  # ~13.8 Gyr = 4.35e17 s
# EdS closed-form cross-check: (2/3)/H0
t0_eds = m.age_of_universe_approx(H0, Omega_m=1.0, Omega_L=0.0, Omega_r=0.0)
assert abs(t0_eds - (2.0/3.0)/H0) / ((2.0/3.0)/H0) < 1e-4, (t0_eds, (2.0/3.0)/H0)

# ---- conformal_time_matter ----
H0c = 2.2e-18
eta_eds = m.conformal_time_matter(1.0, H0c, 1.0)  # pure matter
eta_cf = 2.0 * np.sqrt(1.0) / (H0c * np.sqrt(1.0))
assert abs(eta_eds - eta_cf) / eta_cf < 1e-4, (eta_eds, eta_cf)
# changing the model (Omega_m 1->0.3, add Lambda) changes the value.
# Lowering Omega_m raises the early-time integrand a^-1/2/sqrt(Om), so eta grows.
eta_lcdm = m.conformal_time_matter(1.0, H0c, 0.3, Omega_r=0.0, Omega_L=0.7)
assert abs(eta_lcdm - eta_eds) / eta_eds > 0.1, (eta_lcdm, eta_eds)
assert eta_lcdm > eta_eds, (eta_lcdm, eta_eds)
# smaller a => smaller eta (monotone, integral from 0)
assert m.conformal_time_matter(0.5, H0c, 1.0) < eta_eds

# ---- linear_perturbation_growth_EdS ----
# EdS: D(a) = a exactly
for a in (0.2, 0.5, 1.0):
    D = m.linear_perturbation_growth_EdS(a, Omega_m0=1.0, Omega_L0=0.0)
    assert abs(D - a) < 1e-4, (a, D)
# LCDM growth-suppression g = D/a ~ 0.78 at a=1
D1 = m.linear_perturbation_growth_EdS(1.0, Omega_m0=0.3, Omega_L0=0.7)
g = D1 / 1.0
assert 0.76 < g < 0.80, g

# ---- growth_factor_linear ----
# EdS: D(z)/D(0) = 1/(1+z)
for z in (0.5, 1.0, 3.0):
    Dz = m.growth_factor_linear(1.0, z, Omega_L=0.0)
    assert abs(Dz - 1.0/(1.0+z)) < 1e-4, (z, Dz)
# normalisation at z=0
assert abs(m.growth_factor_linear(0.315, 0.0) - 1.0) < 1e-8
# z=1 LCDM growth < EdS-equivalent normalized? compare to CPT fit value ~ 0.61-0.62
Dz1 = m.growth_factor_linear(0.315, 1.0)
assert 0.59 < Dz1 < 0.64, Dz1
print("group1 asserts passed")
import numpy as np

# ---- sound_horizon_at_decoupling ----
r_s = m.sound_horizon_at_decoupling(67.4, 0.315, 0.0493, 9.2e-5, z_dec=1089.9)
assert 140.0 < r_s < 150.0, r_s  # Planck ~144-147 Mpc
# Eisenstein-Hu fitting-formula cross-check (kept only as validation)
h = 67.4 / 100.0
rs_eh = 147.09 * (0.315*h**2/0.1432)**(-0.25) * (0.0493*h**2/0.02237)**(-0.13)
assert abs(r_s - rs_eh) / rs_eh < 0.05, (r_s, rs_eh)  # within ~5%
# more baryons -> larger R -> lower sound speed -> smaller r_s
r_s_hi_b = m.sound_horizon_at_decoupling(67.4, 0.315, 0.07, 9.2e-5, z_dec=1089.9)
assert r_s_hi_b < r_s, (r_s_hi_b, r_s)

# ---- reionization_optical_depth ----
tau = m.reionization_optical_depth(0.20, 7.7)
assert 0.045 < tau < 0.065, tau  # Planck ~0.054
# z^1.5 scaling (instantaneous reionization)
t1 = m.reionization_optical_depth(0.21, 7.0)
t2 = m.reionization_optical_depth(0.21, 14.0)
assert 2.4 < t2 / t1 < 3.0, t2 / t1  # ~2*sqrt(2)=2.83
# tau scales linearly with n_e0
assert abs(m.reionization_optical_depth(0.40, 7.7) - 2.0*tau) < 1e-6

# ---- cosmo_sigma_r_definition ----
# scale-free P=A k^n -> sigma ~ R^-(n+3)/2; ratio sigma(2R)/sigma(R) = 2^-(n+3)/2
A_amp = 1.0
for n in (-1.0, -2.0, 0.0):
    Pf = lambda k, n=n: A_amp * k**n
    s1 = m.cosmo_sigma_r_definition(1.0, Pf)
    s2 = m.cosmo_sigma_r_definition(2.0, Pf)
    assert abs(s2 / s1 - 2.0**(-(n+3)/2.0)) < 2e-3, (n, s2/s1, 2.0**(-(n+3)/2.0))
# default P_func returns a finite positive number (not the identity pass-through)
sd = m.cosmo_sigma_r_definition(8.0)
assert sd > 0 and np.isfinite(sd) and abs(sd - 8.0) > 1e-6, sd  # NOT returning R
# LCDM-like: tune amplitude so sigma(8 Mpc/h) = 0.81 with P(k)=A k (BBKS-ish rising)
# pick simple P=A k^-1.5 and solve A from one evaluation (linearity sigma ~ sqrt(A))
Pshape = lambda k: k**(-1.5)
sig_at_A1 = m.cosmo_sigma_r_definition(8.0, Pshape)
A_target = (0.81 / sig_at_A1)**2
Ptuned = lambda k: A_target * k**(-1.5)
assert abs(m.cosmo_sigma_r_definition(8.0, Ptuned) - 0.81) < 1e-3, m.cosmo_sigma_r_definition(8.0, Ptuned)

# ---- inflaton_equation_of_motion ----
Gp = 3.0 / (8.0 * np.pi)        # 8 pi G / 3 = 1 (Planck-like units)
m2 = 1e-12
Vf = lambda phi: 0.5 * m2 * phi**2
phi0 = 20.0
H_init = np.sqrt(8.0*np.pi*Gp/3.0 * Vf(phi0))
phidot_sr = -(m2 * phi0) / (3.0 * H_init)   # slow-roll attractor init
t_end = 2e4
t_arr, phi_arr, phidot_arr = m.inflaton_equation_of_motion(Vf, phi0, phidot_sr, (0.0, t_end), G_grav=Gp)
# slow-roll cross-check: phidot tracks -V'/(3H) along the trajectory
idx = len(t_arr) // 3
phi_c = phi_arr[idx]; pd_c = phidot_arr[idx]
rho_c = 0.5*pd_c**2 + Vf(phi_c)
H_c = np.sqrt(8.0*np.pi*Gp/3.0 * rho_c)
sr_pred = -(m2 * phi_c) / (3.0 * H_c)
assert abs(pd_c / sr_pred - 1.0) < 0.02, (pd_c, sr_pred)
# EOM residual ~ 0: phi_ddot + 3 H phidot + V' along the solution
acc = np.gradient(phidot_arr, t_arr)
Harr = np.sqrt(8.0*np.pi*Gp/3.0 * (0.5*phidot_arr**2 + m2*0.5*phi_arr**2))
Vprime = m2 * phi_arr
resid = acc + 3.0*Harr*phidot_arr + Vprime
scale = np.max(np.abs(Vprime))
assert np.max(np.abs(resid)) / scale < 1e-3, np.max(np.abs(resid)) / scale
# large kinetic init deviates from slow roll (ratio far from 1)
t2_, phi2_, pd2_ = m.inflaton_equation_of_motion(Vf, phi0, 50.0*abs(phidot_sr), (0.0, t_end), G_grav=Gp)
j = len(t2_) // 20
H2 = np.sqrt(8.0*np.pi*Gp/3.0*(0.5*pd2_[j]**2 + Vf(phi2_[j])))
sr2 = -(m2*phi2_[j])/(3.0*H2)
assert abs(pd2_[j]/sr2 - 1.0) > 0.1, (pd2_[j], sr2)

# ---- limber_approximation_cl ----
A_p = 2.0; n_p = 1.5; chi1 = 100.0; chi2 = 500.0; W0 = 3.0; l = 200.0
Wk = lambda chi: W0 if (chi1 <= chi <= chi2) else 0.0
Pk = lambda k: A_p * k**(-n_p)
Cl = m.limber_approximation_cl(l, Wk, Pk, chi2)
expo = n_p - 2.0
anal = W0**2 * A_p * (l + 0.5)**(-n_p) * (chi2**(expo+1) - chi1**(expo+1)) / (expo + 1)
assert abs(Cl - anal) / anal < 1e-6, (Cl, anal)
# C_l decreases with l for a red spectrum
Cl_hi = m.limber_approximation_cl(400.0, Wk, Pk, chi2)
assert Cl_hi < Cl, (Cl_hi, Cl)

print("group2 asserts passed")