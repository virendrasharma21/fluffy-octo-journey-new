import numpy as np

# ---- 1. rayleigh_wave_velocity -------------------------------------------------
# Poisson solid nu=0.25 -> v_p = sqrt(3)*v_s, kappa=1/3.  v_R/v_s ~ 0.9194.
vs = 3000.0
vp = np.sqrt(3.0) * vs
vR = rayleigh_wave_velocity(vs, vp)
assert abs(vR / vs - 0.9194) < 2e-3, f"Rayleigh ratio off: {vR/vs}"
assert abs(vR - 2758.0) < 6.0, f"Rayleigh v_R off: {vR}"
# empirical curve-fit cross-check at nu=0.25
emp = (0.862 + 1.14 * 0.25) / 1.25
assert abs(vR / vs - emp) < 4e-3, f"empirical cross-check: {vR/vs} vs {emp}"
# incompressible limit nu->0.5 (kappa->0): v_R/v_s -> 0.9553
vp_inc = 1e7 * vs  # v_p >> v_s  => kappa -> 0
vR_inc = rayleigh_wave_velocity(vs, vp_inc)
assert abs(vR_inc / vs - 0.9553) < 3e-3, f"incompressible limit: {vR_inc/vs}"

# ---- 2. polymer_end_to_end_dna -------------------------------------------------
R = polymer_end_to_end_dna(1000, 0.34e-9, 50e-9)
R2 = R ** 2
assert abs(R2 - 2.9006e-14) < 5e-18, f"WLC <R^2> off: {R2}"
assert abs(R - 1.703e-7) < 5e-10, f"WLC R_rms off: {R}"
# closed-form cross-check
L = 1000 * 0.34e-9
lp = 50e-9
cf = 2 * lp * L - 2 * lp ** 2 * (1 - np.exp(-L / lp))
assert abs(R2 - cf) / cf < 1e-9, f"closed-form mismatch: {R2} vs {cf}"
# rigid-rod limit L << l_p: <R^2> -> L^2
Rr = polymer_end_to_end_dna(2, 0.34e-9, 50e-9)  # L ~ 0.68 nm << 50 nm
Lr = 2 * 0.34e-9
assert abs(Rr ** 2 / Lr ** 2 - 1.0) < 1e-2, f"rigid-rod limit: {Rr**2/Lr**2}"
# ideal-coil limit L >> l_p: <R^2> -> 2 l_p L  (use L/l_p ~ 200, well-resolved by quad)
Rc = polymer_end_to_end_dna(30_000, 0.34e-9, 50e-9)  # L=10.2 um, L/lp=204 >> 1
Lc = 30_000 * 0.34e-9
assert abs(Rc ** 2 / (2 * lp * Lc) - 1.0) < 1e-2, f"ideal-coil limit: {Rc**2/(2*lp*Lc)}"

# ---- 3. bifurcation_hopf -------------------------------------------------------
rad = bifurcation_hopf(1.0, 1.0, 0.1, 0.0, 50.0)
assert abs(rad - 1.0) < 1e-2, f"Hopf limit-cycle radius (r=1) off: {rad}"  # sqrt(r)=1
# subcritical r<0 -> spirals to origin
rad0 = bifurcation_hopf(-0.5, 1.0, 0.3, 0.0, 50.0)
assert rad0 < 1e-2, f"Hopf r=-0.5 should collapse to 0, got {rad0}"
# another supercritical radius: r=4 -> sqrt(4)=2
rad2 = bifurcation_hopf(4.0, 2.0, 0.1, 0.0, 30.0)
assert abs(rad2 - 2.0) < 2e-2, f"Hopf radius (r=4) off: {rad2}"

# ---- 4. method_of_images_charge ------------------------------------------------
q = 1e-9
d = 0.1
# on the grounded plane z=0 -> V=0 exactly
V0 = method_of_images_charge(q, d, (0.0, 0.0, 0.0))
assert abs(V0) < 1e-12, f"V on grounded plane should be 0, got {V0}"
# off-axis point on plane also 0
Voff = method_of_images_charge(q, d, (0.05, 0.03, 0.0))
assert abs(Voff) < 1e-9, f"V on plane (off-axis) should be 0, got {Voff}"
# field point at z=0.05 on axis: V = k q (1/0.05 - 1/0.15)
k = 1.0 / (4.0 * np.pi * epsilon_0)
V_axis = method_of_images_charge(q, d, (0.0, 0.0, 0.05))
V_expect = k * q * (1.0 / 0.05 - 1.0 / 0.15)
assert abs(V_axis - V_expect) < 1e-6 * abs(V_expect), f"axis V off: {V_axis} vs {V_expect}"
assert abs(V_axis - 119.83) < 0.5, f"axis V numeric off: {V_axis}"

# ---- 5. other_fourier_convolution ----------------------------------------------
h = other_fourier_convolution([1, 1, 1], [1, 1, 1])
assert np.allclose(h, [1, 2, 3, 2, 1]), f"triangle conv off: {h}"
# linear convolution must NOT alias to circular [3,3,3]
assert not np.allclose(h[:3], [3, 3, 3]), "should be linear, not circular"
# compare against numpy reference for random signals
fa = np.array([2.0, -1.0, 0.5, 3.0])
ga = np.array([1.0, 0.0, -2.0])
hh = other_fourier_convolution(fa, ga)
assert np.allclose(hh, np.convolve(fa, ga, mode="full")), f"random conv off: {hh}"
assert len(hh) == len(fa) + len(ga) - 1

print("ALL RB21 ASSERTS PASSED")
