import numpy as np

# ---- 1. fast_magnetosonic_speed ---------------------------------------------
vA, cs = 1e5, 5e4
# perpendicular (theta=pi/2): fast = sqrt(vA^2+cs^2), slow = 0
vf_perp = fast_magnetosonic_speed(vA, cs, np.pi / 2, mode='fast')
vs_perp = fast_magnetosonic_speed(vA, cs, np.pi / 2, mode='slow')
assert abs(vf_perp - np.sqrt(vA**2 + cs**2)) < 1.0, vf_perp
assert abs(vs_perp - 0.0) < 1.0, vs_perp
# parallel (theta=0): fast=max(vA,cs)=1e5, slow=min=5e4
vf_par = fast_magnetosonic_speed(vA, cs, 0.0, mode='fast')
vs_par = fast_magnetosonic_speed(vA, cs, 0.0, mode='slow')
assert abs(vf_par - max(vA, cs)) < 1.0, vf_par
assert abs(vs_par - min(vA, cs)) < 1.0, vs_par
# limiting check: fast >= slow always, and fast^2+slow^2 = vA^2+cs^2 (Vieta)
vf = fast_magnetosonic_speed(vA, cs, 0.7, mode='fast')
vs = fast_magnetosonic_speed(vA, cs, 0.7, mode='slow')
assert vf >= vs
assert abs(vf**2 + vs**2 - (vA**2 + cs**2)) < 1.0

# ---- 2. grad_shafranov_flux -------------------------------------------------
# psi(R,Z)=R^2*Z -> Delta*psi = d2psi/dR2 - dpsi/dR/R + d2psi/dZ2
#                              = 2Z - (2RZ)/R + 0 = 0 ; sources zero -> residual ~ 0
psi1 = lambda R, Z: R**2 * Z
res1 = grad_shafranov_flux(psi1, 1.5, Z=0.3, h=1e-4)
assert abs(res1) < 1e-4, res1
# Solov'ev-type non-trivial field with a constant source check:
# psi(R,Z) = R^4/8  -> dpsi/dR=R^3/2, d2psi/dR2=3R^2/2, d2psi/dZ2=0
# Delta*psi = 3R^2/2 - (R^3/2)/R = 3R^2/2 - R^2/2 = R^2.  With p'=FF'=0 residual=R^2.
psi2 = lambda R, Z: R**4 / 8.0
R0 = 2.0
res2 = grad_shafranov_flux(psi2, R0, Z=0.0, h=1e-5)
assert abs(res2 - R0**2) < 1e-2, res2

# ---- 3. mhd_current_from_curl ----------------------------------------------
B0 = 1e-3
# B=(0,B0*x,0): curl_z = dBy/dx = B0 -> J_z = B0/mu0 ~ 795.8
Bfield = lambda x, y, z: np.array([0.0, B0 * x, 0.0])
J = mhd_current_from_curl(Bfield, (0.0, 0.0, 0.0), h=1e-6)
assert abs(J[2] - B0 / mu_0) < 1e-3 * (B0 / mu_0), J
assert abs(J[0]) < 1e-3 and abs(J[1]) < 1e-3, J
expected_Jz = B0 / mu_0
assert abs(expected_Jz - 795.77) < 1.0, expected_Jz
# force-free field B=(sin z, cos z, 0): curl(B) = (-(-sin z), -(? )...) -> curl = B  => J=B/mu0
Bff = lambda x, y, z: np.array([np.sin(z), np.cos(z), 0.0])
z0 = 0.4
Jff = mhd_current_from_curl(Bff, (0.0, 0.0, z0), h=1e-6)
Bval = Bff(0.0, 0.0, z0)
assert np.allclose(Jff, Bval / mu_0, atol=1e-3 * np.max(np.abs(Bval / mu_0)) + 1e-6), (Jff, Bval / mu_0)

# ---- 4. mri_growth_rate -----------------------------------------------------
Om = 1e-7
q = 1.5
# most-unstable wavenumber for Keplerian: k_z v_A = sqrt(15/16)*Omega -> gamma = 0.75*Omega
kvA = np.sqrt(15.0 / 16.0) * Om
g = mri_growth_rate(Om, kvA / 1.0, 1.0, q_shear=q)  # set v_A=1 so k_z=k_z v_A
assert abs(g - 0.75 * Om) < 1e-3 * Om, g
# scan to confirm the maximum is ~0.75*Omega
kk = np.linspace(1e-3 * Om, 2.0 * Om, 2000)
gs = np.array([mri_growth_rate(Om, k, 1.0, q_shear=q) for k in kk])
assert abs(gs.max() - 0.75 * Om) < 1e-2 * Om, gs.max()
# stability limits
assert mri_growth_rate(Om, 0.0, 1.0, q_shear=q) == 0.0
assert mri_growth_rate(Om, 1e3 * Om, 1.0, q_shear=q) == 0.0  # k_z v_A >> Omega stable

# ---- 5. neoclassical_tearing_mode_width ------------------------------------
# Realistic tokamak-scale params: w_sat << r_s. With tiny w_c the bootstrap root is
# RHS ~ Delta'*r_s + bootstrap/w = 0 -> w_sat = bootstrap/(-Delta'*r_s).
Delta_p = -2.0      # 1/m, stabilizing
beta_p = 0.5
eps = 0.04          # sqrt(eps)=0.2
L_q, L_p = 0.05, 0.635
r_s = 0.5
w_c = 1e-4
a_bs = 6.35
w_sat = neoclassical_tearing_mode_width(Delta_p, beta_p, eps, L_q, L_p, w_c, r_s, a_bs=a_bs)
boot = a_bs * beta_p * np.sqrt(eps) * (L_q / L_p)
w_analytic = boot / (-Delta_p * r_s)   # ~0.05 m, ignoring tiny polarization term
assert 0.0 < w_sat < r_s, (w_sat, r_s)
assert abs(w_sat - w_analytic) < 0.02 * w_analytic, (w_sat, w_analytic)
# no bootstrap drive -> no positive saturated width -> w_sat = 0
w_nodrive = neoclassical_tearing_mode_width(Delta_p, beta_p, eps, L_q, L_p, w_c, r_s, a_bs=0.0)
assert w_nodrive == 0.0, w_nodrive

print("all-assertions-passed")
