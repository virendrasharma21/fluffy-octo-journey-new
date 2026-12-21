import numpy as np

# ---- mukhanov_sasaki_equation ----
def zppz_dS(eta):
    return 2.0 / eta**2

k = 1.0
eta_i, eta_f = -1000.0, -0.01
amp = m.mukhanov_sasaki_equation(k, eta_i, eta_f, zppz_dS)
# exact de Sitter super-horizon amplitude
def exact(k, eta):
    return np.exp(-1j * k * eta) * (1 - 1j / (k * eta)) / np.sqrt(2 * k)
amp_ex = abs(exact(k, eta_f))
assert abs(amp - amp_ex) / amp_ex < 1e-4, (amp, amp_ex)
# closer to horizon exit, full mode (intermediate eta_f) also matches exact
eta_f2 = -1.0
amp2 = m.mukhanov_sasaki_equation(k, eta_i, eta_f2, zppz_dS)
amp2_ex = abs(exact(k, eta_f2))
assert abs(amp2 - amp2_ex) / amp2_ex < 1e-4, (amp2, amp2_ex)
# sub-horizon (flat space, z''/z=0): |v| should stay ~ 1/sqrt(2k) (free oscillator)
amp_flat = m.mukhanov_sasaki_equation(k, -50.0, -1.0, lambda eta: 0.0)
assert abs(amp_flat - 1.0 / np.sqrt(2 * k)) < 1e-6, amp_flat
print("mukhanov_sasaki_equation OK", amp, amp_ex, amp_flat)

# ---- scalar_field_equation_of_state ----
V0 = 1.0
# exponential scaling attractor w = lambda^2/3 - 1
lam = 1.0
V = lambda p: V0 * np.exp(-lam * p)
dV = lambda p: -lam * V0 * np.exp(-lam * p)
w = m.scalar_field_equation_of_state(V, dV, 0.0, 0.1, 60.0)
assert abs(w - (lam**2 / 3 - 1)) < 1e-3, (w, lam**2 / 3 - 1)
# lambda=0.5
lam2 = 0.5
V2 = lambda p: V0 * np.exp(-lam2 * p)
dV2 = lambda p: -lam2 * V0 * np.exp(-lam2 * p)
w2 = m.scalar_field_equation_of_state(V2, dV2, 0.0, 0.1, 200.0)
assert abs(w2 - (lam2**2 / 3 - 1)) < 5e-3, (w2, lam2**2 / 3 - 1)
# slow-roll quadratic, V dominated -> w -> -1
m2 = 1e-4
Vq = lambda p: 0.5 * m2 * p**2
dVq = lambda p: m2 * p
w_sr = m.scalar_field_equation_of_state(Vq, dVq, 20.0, 0.0, 5.0)
assert w_sr < -0.99, w_sr
# kinetic dominated -> w -> +1
w_kin = m.scalar_field_equation_of_state(lambda p: 1e-8, lambda p: 0.0, 0.0, 1.0, 0.001)
assert abs(w_kin - 1.0) < 1e-3, w_kin
# dV_func=None path (finite-difference derivative) reproduces attractor
w_fd = m.scalar_field_equation_of_state(V, None, 0.0, 0.1, 60.0)
assert abs(w_fd - (lam**2 / 3 - 1)) < 1e-3, (w_fd, lam**2 / 3 - 1)
print("scalar_field_equation_of_state OK", w, w2, w_sr, w_kin)
