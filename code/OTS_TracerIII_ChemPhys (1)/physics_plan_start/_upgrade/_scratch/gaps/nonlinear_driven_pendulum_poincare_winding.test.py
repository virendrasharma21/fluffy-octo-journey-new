import numpy as np

# Periodic / librating regime: weak drive collapses the stroboscopic map to one fixed point.
per = nonlinear_driven_pendulum_poincare_winding(omega0=1.0, gamma_damp=0.5, F_drive=0.5,
                                                 omega_drive=2.0 / 3.0,
                                                 n_drive_periods=300, n_transient=150)
th_per = np.array(per["poincare_theta"])
# t_eval spans phases 0..n_drive_periods inclusive -> (n_drive_periods + 1 - n_transient) strobe points.
assert per["n_points"] == 300 + 1 - 150, per["n_points"]
# All strobed angles coincide -> tiny spread (period-1 attractor).
assert np.std(th_per) < 1e-3, ("period-1 spread", np.std(th_per))
# Libration (no net rotation): winding number ~ 0.
assert abs(per["winding_number"]) < 1e-2, per["winding_number"]

# Chaotic regime (classic F=1.5): strange-attractor cloud with O(1) spread.
cha = nonlinear_driven_pendulum_poincare_winding(F_drive=1.5, n_drive_periods=600, n_transient=200)
th_cha = np.array(cha["poincare_theta"])
assert np.std(th_cha) > 0.3, ("chaotic spread too small", np.std(th_cha))
# Poincare points stay wrapped in (-pi, pi].
assert th_cha.min() >= -np.pi - 1e-9 and th_cha.max() <= np.pi + 1e-9

print("OK driven pendulum:",
      "per_std=%.2e" % np.std(th_per),
      "cha_std=%.3f" % np.std(th_cha),
      "winding_per=%.2e" % per["winding_number"])
