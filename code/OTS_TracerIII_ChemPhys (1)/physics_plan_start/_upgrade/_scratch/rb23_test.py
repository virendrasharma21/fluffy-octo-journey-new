import math

# ---- bifurcation_saddle_node ----
# r=-1, x0=0, T=20 -> approaches stable fixed point x* = -1.0
xT = m.bifurcation_saddle_node(-1.0, 0.0, T=20.0, n_steps=2000)
assert abs(xT - (-1.0)) < 1e-3, f"saddle-node stable FP: {xT}"
# Closed-form fixed points cross-check: r+x^2=0 -> x*=+-sqrt(-r)=+-1 for r=-1
assert abs((-math.sqrt(1.0)) - (-1.0)) < 1e-12
# Critical slowing-down: r=+0.25, x0=0 diverges with blow-up time t*=pi.
# Integrating only to T=2 (< pi) must stay finite (not the blow-up sentinel).
xfin = m.bifurcation_saddle_node(0.25, 0.0, T=2.0, n_steps=2000)
assert math.isfinite(xfin) and xfin < 1e5, f"pre-blowup finite: {xfin}"
# tan-based closed form for r>0: x(t)=sqrt(r)*tan(sqrt(r)*t) from x0=0.
xclosed = math.sqrt(0.25) * math.tan(math.sqrt(0.25) * 2.0)
assert abs(xfin - xclosed) < 1e-3, f"saddle-node tan closed form: {xfin} vs {xclosed}"
# trajectory mode returns arrays
t_arr, x_arr = m.bifurcation_saddle_node(-1.0, 0.0, T=20.0, n_steps=50, return_trajectory=True)
assert len(t_arr) == 50 and abs(x_arr[-1] - (-1.0)) < 1e-2

# ---- tent_map (Lyapunov exponent via Birkhoff average) ----
lam = m.tent_map(0.123, r_param=2.0, N=100000)
assert abs(lam - math.log(2.0)) < 1e-6, f"tent Lyapunov: {lam} vs ln2={math.log(2.0)}"
assert lam > 0.0  # positive => chaotic
# Limiting/marginal case r=1 -> lambda = ln(1) = 0
lam1 = m.tent_map(0.137, r_param=1.0, N=20000)
assert abs(lam1 - 0.0) < 1e-9, f"tent marginal: {lam1}"
# Backward-compatible single iterate
assert abs(m.tent_map(0.3, return_iterate=True) - 0.6) < 1e-12
assert abs(m.tent_map(0.8, r_param=2.0, return_iterate=True) - 0.4) < 1e-12

# ---- ramachandran_energy ----
# V_coup=0 reproduces the original separable value exactly
E_sep = m.ramachandran_energy(0.4, -0.7, V0_phi=1.0, V0_psi=2.0)
E_ref = 1.0 * (1 - math.cos(3*0.4))/2 + 2.0 * (1 - math.cos(3*(-0.7)))/2
assert abs(E_sep - E_ref) < 1e-12, f"separable reproduce: {E_sep} vs {E_ref}"
# Both barrier tops: E(pi/3, pi/3) with unit barriers = 1.0 + 1.0 = 2.0
# (cos(3*pi/3)=cos(pi)=-1 -> (1-(-1))/2 = 1 per angle, two angles)
E_top = m.ramachandran_energy(math.pi/3, math.pi/3, 1.0, 1.0)
assert abs(E_top - 2.0) < 1e-9, f"barrier top E: {E_top}"
# Torque (analytic derivative) vanishes at phi=psi=0 minimum
E0, tphi0, tpsi0 = m.ramachandran_energy(0.0, 0.0, 1.0, 1.0, return_torque=True)
assert abs(E0) < 1e-12 and abs(tphi0) < 1e-9 and abs(tpsi0) < 1e-9, f"min torque: {tphi0},{tpsi0}"
# Torque closed-form cross-check at generic phi (V_coup=0): tau_phi=-(3 Vp/2) sin(3 phi)
phi_t = 0.5
E1, tphi1, tpsi1 = m.ramachandran_energy(phi_t, 0.2, V0_phi=1.3, V0_psi=1.0, return_torque=True)
tphi_expected = -(3 * 1.3 / 2) * math.sin(3 * phi_t)
assert abs(tphi1 - tphi_expected) < 1e-9, f"tau_phi: {tphi1} vs {tphi_expected}"
# Coupling shifts the energy by V_coup*cos(phi-psi)
E_c = m.ramachandran_energy(0.4, -0.7, 1.0, 2.0, V_coup=0.5)
assert abs(E_c - (E_ref + 0.5*math.cos(0.4 - (-0.7)))) < 1e-12

print("ALL_ASSERTS_OK")
