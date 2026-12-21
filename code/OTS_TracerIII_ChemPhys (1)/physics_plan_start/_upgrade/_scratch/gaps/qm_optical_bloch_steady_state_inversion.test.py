import numpy as np

def w_ss_analytic(Omega, delta, gamma):
    s = (2.0 * delta / gamma) ** 2
    return -(1.0 + s) / (1.0 + s + 2.0 * (Omega / gamma) ** 2)

# On resonance, Omega = gamma -> w_ss = -1/3, rho_ee = 1/3.
r = qm_optical_bloch_steady_state_inversion(rabi_freq=1.0, detuning=0.0, gamma_decay=1.0)
assert abs(r["w_steady"] - (-1.0 / 3.0)) < 1e-4, r["w_steady"]
assert abs(r["rho_ee"] - (1.0 / 3.0)) < 1e-4, r["rho_ee"]
# On resonance, real-frame steady coherence u must vanish (delta=0 decouples u from the drive).
assert abs(r["u_steady"]) < 1e-4, r["u_steady"]

# Off-resonant, arbitrary parameters: compare to the full analytic steady state.
for Omega, delta, gamma in [(2.0, 1.5, 1.0), (0.5, 3.0, 2.0), (5.0, 0.0, 1.0)]:
    rr = qm_optical_bloch_steady_state_inversion(Omega, delta, gamma, t_max_factor=120.0)
    expect = w_ss_analytic(Omega, delta, gamma)
    assert abs(rr["w_steady"] - expect) < 2e-3, (Omega, delta, gamma, rr["w_steady"], expect)

# Strong saturation drives the population toward 1/2.
sat = qm_optical_bloch_steady_state_inversion(rabi_freq=50.0, detuning=0.0, gamma_decay=1.0)
assert sat["rho_ee"] > 0.49, sat["rho_ee"]

# Population must be a valid probability throughout.
assert 0.0 <= r["rho_ee"] <= 0.5 + 1e-9
print("OK optical Bloch: w_ss(res)=%.4f rho_ee=%.4f sat_rho_ee=%.4f" %
      (r["w_steady"], r["rho_ee"], sat["rho_ee"]))
