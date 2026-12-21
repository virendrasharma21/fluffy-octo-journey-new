import numpy as np
from scipy import special

# Complex Langmuir eigenfrequency from root-finding the full kinetic dispersion relation.
w = cm_vlasov_complex_root(0.3, omega_pe=1.0, v_th_e=1.0)

# It must actually solve eps(omega,k)=0 (residual ~ 0).
def eps(omega, kld, omega_pe=1.0, v_th=1.0):
    lam_D = v_th / omega_pe
    k = kld / lam_D
    zeta = omega / (np.sqrt(2.0) * k * v_th)
    Z = 1j * np.sqrt(np.pi) * special.wofz(zeta)
    return 1.0 + (1.0 / (k * k * lam_D * lam_D)) * (1.0 + zeta * Z)

assert abs(eps(w, 0.3)) < 1e-7, abs(eps(w, 0.3))

# Real part near Bohm-Gross 1 + 1.5*(k lambda_D)^2 = 1.135, with a small upward kinetic shift.
assert 1.10 < w.real < 1.25, w.real
# Landau damping: imaginary part negative and small at k lambda_D = 0.3.
assert -0.05 < w.imag < 0.0, w.imag

# Stronger wavenumber -> stronger (more negative) damping.
w2 = cm_vlasov_complex_root(0.5, omega_pe=1.0, v_th_e=1.0)
assert abs(eps(w2, 0.5)) < 1e-6
assert w2.imag < w.imag, (w.imag, w2.imag)        # more damping at larger k lambda_D
assert w2.real > w.real                            # frequency increases with k

# Weak-damping limit: small k lambda_D -> nearly undamped, omega_r -> omega_pe.
w3 = cm_vlasov_complex_root(0.15, omega_pe=1.0, v_th_e=1.0)
assert abs(eps(w3, 0.15)) < 1e-6
assert w3.imag < 0.0 and w3.imag > w2.imag         # less damping than k lambda_D=0.5
assert abs(w3.real - 1.0) < abs(w.real - 1.0)      # closer to omega_pe than k lambda_D=0.3

# Cross-check the weak-damping closed form (Landau): gamma ~ -sqrt(pi/8)(omega_pe/(k lambda_D)^3)
# * exp(-1/(2 (k lambda_D)^2) - 3/2) at small k lambda_D, same order of magnitude as the root.
kld = 0.3
gamma_closed = -np.sqrt(np.pi / 8.0) / kld**3 * np.exp(-1.0 / (2.0 * kld**2) - 1.5)
assert abs(w.imag - gamma_closed) < 0.02, (w.imag, gamma_closed)

print("OK cm_vlasov_complex_root: omega(kld=0.3)=%.4f%+.4fj, omega(0.5)=%.4f%+.4fj, |eps|=%.1e"
      % (w.real, w.imag, w2.real, w2.imag, abs(eps(w, 0.3))))
