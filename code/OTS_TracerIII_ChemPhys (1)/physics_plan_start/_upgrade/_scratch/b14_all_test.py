# ---------- plate_bending_deflection ----------
# proposed_check: a=b=1, q=1, D=1, centre (0.5,0.5), n_terms>=21 -> w ~ 0.00406
w_center = m.plate_bending_deflection(1.0, 1.0, 1.0, 0.5, 0.5, n_terms=49)
assert abs(w_center - 0.00406) < 5e-5, f"center deflection {w_center}"
# tighter known value of the truncated/converged series ~ 0.0040624
assert abs(w_center - 0.0040624) < 2e-4, f"center deflection precise {w_center}"
# simply-supported edges: deflection -> 0 at x=0 and x=a
assert abs(m.plate_bending_deflection(1.0, 1.0, 1.0, 0.0, 0.5, n_terms=21)) < 1e-12
assert abs(m.plate_bending_deflection(1.0, 1.0, 1.0, 1.0, 0.5, n_terms=21)) < 1e-12
# linearity in q and a^4/D scaling
w2 = m.plate_bending_deflection(3.0, 2.0, 5.0, 1.0, 1.0, n_terms=49)
assert abs(w2 - 0.00406 * 3.0 * 2.0**4 / 5.0) < 5e-5 * 3.0 * 2.0**4 / 5.0
# rectangular plate b != a still callable and finite, centre is a max-ish positive value
wr = m.plate_bending_deflection(1.0, 1.0, 1.0, 0.5, 0.75, b_plate=1.5, n_terms=49)
assert np.isfinite(wr) and wr > 0

# ---------- kelvin_voigt_creep ----------
G = 2e9; eta = 1e10; tau = eta / G  # 5 s
sigma0 = 1e6
# step load via float -> closed form sigma0/G*(1-e^{-t/tau})
eps_t = m.kelvin_voigt_creep(sigma0, G, eta, 5.0)
expected = sigma0 / G * (1 - math.exp(-5.0 / tau))
assert abs(eps_t - expected) < 1e-3 * abs(expected), f"KV step {eps_t} vs {expected}"
# proposed_check exact number
assert abs(eps_t - 3.1606e-4) < 1e-6, f"KV value {eps_t}"
# t=0 -> 0
assert m.kelvin_voigt_creep(sigma0, G, eta, 0.0) == 0.0
# step load via callable matches float path
eps_cb = m.kelvin_voigt_creep(lambda t: sigma0, G, eta, 5.0)
assert abs(eps_cb - eps_t) < 1e-9
# long-time limit -> sigma0/G (fully relaxed elastic strain)
eps_inf = m.kelvin_voigt_creep(sigma0, G, eta, 60.0)
assert abs(eps_inf - sigma0 / G) < 1e-4 * sigma0 / G
# sinusoidal load steady-state amplitude: integrate many periods, check peak ~ sigma0/(G*sqrt(1+(w*tau)^2))
w_ang = 0.5  # rad/s
amp_theory = sigma0 / (G * math.sqrt(1 + (w_ang * tau) ** 2))
ts = np.linspace(80.0, 80.0 + 2 * math.pi / w_ang, 60)  # one period in steady state
vals = [m.kelvin_voigt_creep(lambda t: sigma0 * math.sin(w_ang * t), G, eta, float(tt)) for tt in ts]
amp_num = (max(vals) - min(vals)) / 2.0
assert abs(amp_num - amp_theory) < 0.05 * amp_theory, f"KV sine amp {amp_num} vs {amp_theory}"

# ---------- standard_linear_solid_relaxation ----------
Gi = 1e6; G1 = 5e6; tau1 = 2.0
# step strain (default) -> relaxation modulus closed form
Gmod = m.standard_linear_solid_relaxation(Gi, G1, tau1, 2.0)
expected_G = Gi + G1 * math.exp(-1.0)
assert abs(Gmod - expected_G) < 1e-6 * expected_G, f"SLS modulus {Gmod} vs {expected_G}"
assert abs(Gmod - 2.83940e6) < 1e3, f"SLS value {Gmod}"
# t=0 -> G_inf+G_1 (instantaneous modulus)
assert abs(m.standard_linear_solid_relaxation(Gi, G1, tau1, 0.0) - (Gi + G1)) < 1.0
# Boltzmann integral with explicit step strain (eps_func const) reproduces eps0*G(t)
eps0 = 3.0
sig_step = m.standard_linear_solid_relaxation(Gi, G1, tau1, 2.0, eps_func=lambda s: eps0)
assert abs(sig_step - eps0 * expected_G) < 1e-3 * eps0 * expected_G, f"SLS step int {sig_step}"
# ramp strain eps=rate*t -> sigma = G_inf*rate*t + G1*rate*tau1*(1-e^{-t/tau1})
rate = 0.01
T = 3.0
sig_ramp = m.standard_linear_solid_relaxation(Gi, G1, tau1, T, eps_func=lambda s: rate * s)
sig_ramp_th = Gi * rate * T + G1 * rate * tau1 * (1 - math.exp(-T / tau1))
assert abs(sig_ramp - sig_ramp_th) < 1e-3 * sig_ramp_th, f"SLS ramp {sig_ramp} vs {sig_ramp_th}"

print("all asserts passed")
