import numpy as np

# ---------------- shockley_queisser_limit ----------------
eta = m.shockley_queisser_limit(1.34, T_sun=6000.0, T_cell=300.0)
print("SQ eta(1.34,6000):", eta)
assert 0.28 < eta < 0.40, eta
eta_si = m.shockley_queisser_limit(1.1, T_sun=6000.0, T_cell=300.0)
print("SQ eta(1.1):", eta_si)
assert 0.25 < eta_si < 0.40, eta_si
# monotonic-ish: very small or very large gap gives lower efficiency than peak
eta_lo = m.shockley_queisser_limit(0.5, T_sun=6000.0, T_cell=300.0)
eta_hi = m.shockley_queisser_limit(2.5, T_sun=6000.0, T_cell=300.0)
print("SQ eta(0.5):", eta_lo, " eta(2.5):", eta_hi)
assert eta_lo < eta and eta_hi < eta, (eta_lo, eta, eta_hi)
print("SQ OK")

# ---------------- xenon_poisoning_equilibrium ----------------
Sigma_f = 10.0          # m^-1
phi = 1e18              # m^-2 s^-1
sigma_a_Xe = 2.65e-22   # m^2 (~2.65e6 barn)
lambda_Xe = np.log(2)/(9.14*3600.0)
lambda_I = np.log(2)/(6.57*3600.0)
gamma_Xe = 0.003; gamma_I = 0.063
N_eq_closed = (gamma_I + gamma_Xe)*Sigma_f*phi/(lambda_Xe + sigma_a_Xe*phi)
N_eq_num = m.xenon_poisoning_equilibrium(Sigma_f, phi, sigma_a_Xe, lambda_Xe, lambda_I,
                                         gamma_Xe, gamma_I)
print("Xe eq num:", N_eq_num, " closed:", N_eq_closed)
assert abs(N_eq_num - N_eq_closed)/N_eq_closed < 1e-3, (N_eq_num, N_eq_closed)

# post-shutdown transient: start from equilibrium, step flux to 0; Xe must peak then decay
def phi_step(t):
    return phi if t < 0.0 else 0.0
# build equilibrium initial condition for I and Xe
N_I_eq = gamma_I*Sigma_f*phi/lambda_I
N0 = (N_I_eq, N_eq_closed)
hours = np.array([0.0, 2.0, 5.0, 8.0, 10.0, 12.0, 20.0, 40.0])*3600.0
traj = m.xenon_poisoning_equilibrium(Sigma_f, phi, sigma_a_Xe, lambda_Xe, lambda_I,
                                     gamma_Xe, gamma_I, t_eval=hours,
                                     phi_func=lambda t: 0.0, N0=N0)
print("Xe transient (x1e? ):", traj/N_eq_closed)
# peak should exceed the equilibrium value (the xenon pit on the reactivity, peak on N_Xe)
assert traj.max() > N_eq_closed, (traj.max(), N_eq_closed)
# peak occurs at intermediate time (not t=0, not the last point)
ipk = int(np.argmax(traj))
assert 0 < ipk < len(traj)-1, ipk
# late-time decays toward zero
assert traj[-1] < traj[ipk]
print("Xe OK peak/eq=", traj.max()/N_eq_closed, " peak at h=", hours[ipk]/3600.0)

# ---------------- decay_heat_way_wigner ----------------
P0 = 3e9; ts = 10.0; Top = 1e7
closed = 0.066*P0*(ts**(-0.2) - (ts+Top)**(-0.2))
num = m.decay_heat_way_wigner(P0, ts, Top)
print("decay num:", num, " closed:", closed)
assert abs(num - closed)/closed < 1e-3, (num, closed)
assert 0.9e8 < num < 1.3e8, num
# another point
c2 = 0.066*P0*(100.0**(-0.2) - (100.0+Top)**(-0.2))
n2 = m.decay_heat_way_wigner(P0, 100.0, Top)
assert abs(n2-c2)/c2 < 1e-3
print("decay OK")

# ---------------- waveguide_group_velocity ----------------
cc = m.c
omega_c = 2*np.pi*5e9
omega = 2.0*omega_c
vg = m.waveguide_group_velocity(omega, omega_c)
expected = cc*np.sqrt(1.0 - (omega_c/omega)**2)  # = c*sqrt(3)/2
print("vg waveguide:", vg, " expected:", expected)
assert abs(vg - expected)/expected < 1e-4, (vg, expected)
assert abs(vg - cc*np.sqrt(3)/2) < 1e-3*cc
# linear medium omega = c k -> vg = c exactly
vg_lin = m.waveguide_group_velocity(omega, omega_c, dispersion=lambda k: cc*k)
assert abs(vg_lin - cc)/cc < 1e-5, vg_lin
print("vg OK")

# ---------------- applied_neutron_moderation_ratio ----------------
xi_C = m.applied_neutron_moderation_ratio(12)
print("xi carbon:", xi_C)
assert abs(xi_C - 0.158) < 2e-3, xi_C
xi_H = m.applied_neutron_moderation_ratio(1)
assert abs(xi_H - 1.0) < 1e-9, xi_H
# closed-form cross-check for an arbitrary A
A = 16.0
alpha = ((A-1)/(A+1))**2
closed_xi = 1 + alpha*np.log(alpha)/(1-alpha)
assert abs(m.applied_neutron_moderation_ratio(A) - closed_xi) < 1e-4
print("xi OK")

print("ALL GROUP2 OK")
