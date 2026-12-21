import numpy as np
from scipy import special

# ---- 1. adiabatic compressibility -------------------------------------------
gamma = 5.0 / 3.0
ks = stat_mech_adiabatic_compressibility(P=1e5, gamma=gamma)
assert abs(ks - 1.0 / (gamma * 1e5)) < 1e-9, f"kappa_S={ks}"          # 6e-6 /Pa
# limiting/cross-check: ratio kappa_S/kappa_T = 1/gamma = Cv/Cp = 0.6
kt = stat_mech_isothermal_compressibility(P=1e5, T=300.0)
assert abs(ks / kt - 1.0 / gamma) < 1e-6, f"ratio={ks/kt}"
# back-compat degenerate path still works
assert abs(stat_mech_adiabatic_compressibility(V=2.0, dV_dP_S=-1.0e-5) - 5e-6) < 1e-15

# ---- 2. microcanonical entropy ----------------------------------------------
# Honest path on a quadratic Hamiltonian H=sum p^2/2m, small N_dof via Monte Carlo,
# cross-checked against the analytic n-ball (= exact value of the Sigma(E) integral).
m_arg = 1.0
N_dof = 4
def Hquad(p):
    return float(np.sum(np.asarray(p) ** 2) / (2.0 * m_arg))
E0 = 2.0
dE = 1e-3 * E0
R = np.sqrt(2.0 * m_arg * E0) * 1.2
bounds = [(-R, R)] * N_dof
S_mc = stat_mech_entropy_microcanonical(E=E0, delta_E=dE, hamiltonian=Hquad,
                                        N_dof=N_dof, bounds=bounds, n_mc=300000, seed=1)
# analytic omega for H=sum p^2/2m, n dof: Sigma=(2 m)^{n/2} Vol_n-ball(sqrt(E)); omega=dSigma/dE
n = N_dof
lnSigma = (n / 2.0) * np.log(2.0 * m_arg) + (n / 2.0) * np.log(np.pi) - special.gammaln(n / 2.0 + 1) + (n / 2.0) * np.log(E0)
ln_omega = lnSigma + np.log(n / (2.0 * E0))
S_exact = k_B * (ln_omega + np.log(dE))
assert abs(S_mc - S_exact) < 0.05 * abs(S_exact), f"S_mc={S_mc} S_exact={S_exact}"
# Sackur-Tetrode cross-check via the same n-ball formula in the thermodynamic limit
N = 10000; V = 1e-6 * N; mm = m_p * 40.0; T = 300.0; E = 1.5 * N * k_B * T; dEg = 1e-3 * E
d = 3 * N
lnSig = N*np.log(V) - special.gammaln(N+1) - d*np.log(h) + (d/2)*np.log(np.pi) - special.gammaln(d/2+1) + (d/2)*np.log(2*mm*E)
ln_om = lnSig + np.log(d/(2*E))
S_micro = k_B*(ln_om + np.log(dEg))
S_ST = N*k_B*(np.log((V/N)*(4*np.pi*mm*E/(3*N*h**2))**1.5) + 2.5)
assert abs(S_micro - S_ST)/(N*k_B) < 1e-2, f"diff/Nk_B={abs(S_micro-S_ST)/(N*k_B)}"
# back-compat path
assert abs(stat_mech_entropy_microcanonical(E=1.0, omega_E=1e30, delta_E=1.0) - k_B*np.log(1e30)) < 1e-30

# ---- 3. isothermal compressibility ------------------------------------------
kt2 = stat_mech_isothermal_compressibility(P=1e5, T=300.0)
assert abs(kt2 - 1e-5) < 1e-10, f"kappa_T={kt2}"                        # 1/P
# van der Waals: kappa_T larger than ideal near liquid-like densities (cross-check sign/behaviour)
a_vdw, b_vdw, nmol, Rg, Tt = 0.1, 5e-5, 1.0, R_gas, 300.0
def vdw_V(P, T):
    from scipy import optimize
    # solve (P + a n^2/V^2)(V - n b) = n R T for V near ideal guess
    g = nmol * Rg * T / P
    return float(optimize.brentq(lambda V: (P + a_vdw*nmol**2/V**2)*(V - nmol*b_vdw) - nmol*Rg*T,
                                 1.1*nmol*b_vdw, 10*g))
kt_vdw = stat_mech_isothermal_compressibility(eos_V=vdw_V, P=1e5, T=Tt)
assert kt_vdw > 0, f"kappa_T(vdW)={kt_vdw}"
# back-compat
assert abs(stat_mech_isothermal_compressibility(V=2.0, dV_dP_T=-2.0e-5) - 1e-5) < 1e-15

# ---- 4. k-core threshold -----------------------------------------------------
r3 = stat_mech_k_core_decomposition_threshold(k=3)
assert abs(r3['c_threshold'] - 3.351) < 0.01, f"c_3={r3['c_threshold']}"
assert abs(r3['order_param_jump'] - 0.268) < 0.01, f"jump={r3['order_param_jump']}"
assert r3['continuous'] is False
# limiting case k=2 -> ordinary percolation, c=1, continuous, no jump
r2 = stat_mech_k_core_decomposition_threshold(k=2)
assert abs(r2['c_threshold'] - 1.0) < 1e-9 and r2['continuous'] is True and r2['order_param_jump'] == 0.0

# ---- 5. mean-field Curie temperature ----------------------------------------
Tc = stat_mech_mf_tc_fn(z=6, J=1e-21, S=0.5)
kTc_expected = 6 * 1e-21 * 0.5 * 1.5 / 3.0          # zJ S(S+1)/3 = 1.5e-21
assert abs(Tc - kTc_expected / k_B) < 1e-6 * (kTc_expected / k_B), f"Tc={Tc}"
# limiting/cross-check: beyond-MF (SC Watson) lowers Tc
Tc_sc = stat_mech_mf_tc_fn(z=6, J=1e-21, S=0.5, lattice='sc')
assert Tc_sc < Tc, f"Tc_sc={Tc_sc} not < Tc={Tc}"
assert abs(Tc / Tc_sc - 1.5164) < 0.01, f"Watson ratio={Tc/Tc_sc}"   # W ~ 1.5164

print("ALL_RB44_OK")
