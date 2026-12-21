# Second-order trace structure function / K / epsilon from the model spectrum
# E(k) = a k^4 exp(-b k^2), which has CLOSED-FORM Gaussian moments to check against.
import math as _math

a, b, nu = 1.0, 1.0, 0.01
sqrt_pi = _math.sqrt(_math.pi)

# Analytic moments of E(k)=a k^4 exp(-b k^2):
K_exact   = a * (3.0/8.0)  * sqrt_pi * b**(-2.5)          # integral_0^inf E dk
m2_exact  = a * (15.0/16.0)* sqrt_pi * b**(-3.5)          # integral_0^inf k^2 E dk
eps_exact = 2.0 * nu * m2_exact

# ---- small r: D_ii(r) -> r^2 * epsilon / (3 nu) ----
r_small = 1e-3
D_small, K, eps = turbulence_structure_function_s2_from_spectrum(r_small, nu, a, b)
assert abs(K - K_exact) / K_exact < 1e-4, f"K mismatch: {K} vs {K_exact}"
assert abs(eps - eps_exact) / eps_exact < 1e-4, f"epsilon mismatch: {eps} vs {eps_exact}"
D_small_pred = r_small**2 * eps / (3.0 * nu)
assert abs(D_small - D_small_pred) / D_small_pred < 1e-3, (
    f"small-r D_ii {D_small} vs predicted {D_small_pred}")

# ---- large r: D_ii(r) -> 4 K ----
r_big = 50.0
D_big, _, _ = turbulence_structure_function_s2_from_spectrum(r_big, nu, a, b)
assert abs(D_big - 4.0 * K_exact) / (4.0 * K_exact) < 1e-3, (
    f"large-r D_ii {D_big} vs 4K {4*K_exact}")

# Monotone growth from small to large separation, bounded by the saturation value.
D_mid, _, _ = turbulence_structure_function_s2_from_spectrum(1.0, nu, a, b)
assert D_small < D_mid < D_big <= 4.0 * K_exact * 1.001

print(f"K={K:.5f} (exact {K_exact:.5f}); eps={eps:.6f} (exact {eps_exact:.6f}); "
      f"D_ii(small)={D_small:.3e} ~ {D_small_pred:.3e}; D_ii(big)={D_big:.4f} ~ 4K={4*K_exact:.4f}")
